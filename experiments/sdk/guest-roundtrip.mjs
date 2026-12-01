import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createKernel, MemoryFs } from 'unkernel/node';

const before = 'carryos baseline input\n';
const addition = 'edited inside Debian\n'; // Same fixture as the Edge baseline.
const files = new MemoryFs({ 'test.txt': before });
const vm = await createKernel({ mounts: { '/work': files } });

try {
  const edit = await vm.exec('sh', ['-c',
    'cat /work/test.txt && printf "%s" "$1" >> /work/test.txt',
    'carryos', addition]);
  assert.equal(edit.exitCode, 0, edit.stderr);
  assert.equal(edit.stdout, before);
  const bytes = files.readFile('/test.txt');
  assert.equal(new TextDecoder().decode(bytes), before + addition);
  const hash = createHash('sha256').update(bytes).digest('hex');
  assert.equal(hash, '2bdea15341281300e4d47db48e360856126f46e73ac16198f9a44deddee1ed6e');
  console.log('Guest edit verified:', bytes.length, 'bytes, SHA-256', hash);
} finally {
  await vm.stop();
}
