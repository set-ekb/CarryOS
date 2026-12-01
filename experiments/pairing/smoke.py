from playwright.sync_api import sync_playwright,expect
import hashlib
import os
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_BIN'), headless=True)
 desk=b.new_context().new_page()
 phone=b.new_context()
 d=desk
 d.goto('http://127.0.0.1:8123')
 link=d.locator('#link')
 expect(link).to_be_visible()
 invite=link.get_attribute('href')
 m=phone.new_page()
 m.goto(invite)
 m.locator('#approve').click()
 expect(d.locator('#status')).to_have_text('Запись подтверждена',timeout=30000)
 expected='carryos baseline input\nedited inside Linux\n'
 assert d.locator('#output').inner_text()==hashlib.sha256(expected.encode()).hexdigest()
 m.reload()
 assert m.locator('#output').text_content()==expected
 replay=b.new_context().new_page()
 replay.goto(invite)
 replay.locator('#approve').click()
 expect(replay.locator('#status')).to_have_text('Сеанс закрыт без подтверждения')
 print('PASS chromium',b.version,'bytes',len(expected),'sha256',hashlib.sha256(expected.encode()).hexdigest(),'reload and replay passed')
