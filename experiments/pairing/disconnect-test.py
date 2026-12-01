"""Run against the local HTTPS relay configured in the pairing README."""
import hashlib
import io
import json
import os
import subprocess
from urllib.parse import urlsplit

import zxingcpp
from PIL import Image
from playwright.sync_api import expect, sync_playwright

origin = os.environ["PUBLIC_ORIGIN"]
# This test client deliberately withholds the save receipt. In silent mode it
# keeps the TCP socket open and stops responding to protocol-level pings.
peer = """
import WebSocket from 'ws';
import {readFileSync} from 'node:fs';
const options=JSON.parse(readFileSync(0,'utf8'));
const s=new WebSocket(options.origin.replace(/^https:/,'wss:')+'/mobile',{
  origin:options.origin, ca:readFileSync(process.env.TLS_CERT), autoPong:options.mode==='desktop-silent'
});
s.on('open',()=>s.send(JSON.stringify({type:'approve',token:options.token})));
s.on('message',bytes=>{
  const m=JSON.parse(bytes);
  if(m.type==='ready') s.send(JSON.stringify({type:'file',text:'carryos baseline input\\n'}));
  if(m.type==='save'){
    console.log('SAVE_RECEIVED');
    if(options.mode==='close') s.close();
  }
});
"""
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path=os.getenv("CHROMIUM_BIN"),
        args=["--ignore-certificate-errors-spki-list=" + os.environ["TEST_SPKI"]],
    )
    for mode in ("complete", "close", "silent", "desktop-silent"):
        desktop = browser.new_page()
        if mode == "desktop-silent":
            # Drop inbound application frames after the guest has sent its edit.
            # Keep the actual TLS socket and the mobile peer alive.
            def cut_return_path(route):
                relay = route.connect_to_server()
                cut = False
                def from_desktop(frame):
                    nonlocal cut
                    if json.loads(frame)["type"] == "save":
                        cut = True
                    relay.send(frame)
                route.on_message(from_desktop)
                relay.on_message(lambda frame: None if cut else route.send(frame))
            desktop.route_web_socket("**/desktop", cut_return_path)
        desktop.goto(origin)
        qr = desktop.locator("#qr")
        expect(qr).to_be_visible()
        bitmap = Image.open(io.BytesIO(qr.screenshot()))
        invite = zxingcpp.read_barcode(bitmap).text
        assert invite == desktop.locator("#link").get_attribute("href")
        if mode == "complete":
            mobile = browser.new_page()
            mobile.goto(invite)
            mobile.locator("#approve").click()
            expect(desktop.locator("#status")).to_have_text("Запись подтверждена")
            mobile.reload()
            saved = mobile.locator("#output").text_content()
            assert saved == "carryos baseline input\nedited inside Linux\n"
            assert hashlib.sha256(saved.encode()).hexdigest() == desktop.locator("#output").text_content()
            # A fresh desktop must start from the phone's acknowledged revision.
            other = browser.new_page()
            other.goto(origin)
            qr2 = other.locator("#qr")
            expect(qr2).to_be_visible()
            second_invite = zxingcpp.read_barcode(Image.open(io.BytesIO(qr2.screenshot()))).text
            assert second_invite != invite
            mobile.goto(second_invite)
            mobile.locator("#approve").click()
            expect(other.locator("#status")).to_have_text("Запись подтверждена")
            mobile.reload()
            second = mobile.locator("#output").text_content()
            assert second == saved + "edited inside Linux\n"
            assert hashlib.sha256(second.encode()).hexdigest() == other.locator("#output").text_content()
            expect(other.locator("body")).to_have_attribute("data-guest","stopped")
            other.close()
            mobile.close()
            print("PASS second desktop", len(second.encode()), "bytes", flush=True)
        else:
            with subprocess.Popen(["node","--input-type=module","-e",peer],
                                  stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
                try:
                    proc.stdin.write(json.dumps(dict(origin=origin, token=urlsplit(invite).fragment, mode=mode)))
                    proc.stdin.close()
                    expect(desktop.locator("#status")).to_have_text("Сеанс закрыт без подтверждения",timeout=21000)
                    assert desktop.locator("#output").text_content() == ""
                    if mode == "desktop-silent":
                        expect(desktop.locator("body")).to_have_attribute("data-disconnect","relay-timeout")
                    assert proc.wait(timeout=3) == 0
                    assert proc.stdout.read().strip() == "SAVE_RECEIVED"
                finally:
                    if proc.poll() is None:
                        proc.kill()
        expect(desktop.locator("body")).to_have_attribute("data-guest","stopped")
        desktop.close()
        print("PASS", mode, flush=True)
    browser.close()
