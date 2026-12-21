import fs from 'node:fs';

// Local validation helper. The expression file must be explicitly supplied.
const [port = '9231', expressionFile, screenshotPath] = process.argv.slice(2);
if (!/^\d+$/.test(port) || !expressionFile) {
  console.error('Usage: node inspect-electron.mjs <localhost-port> <expression-file>');
  process.exit(2);
}
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const pages = targets.filter(target => target.type === 'page');
if (pages.length !== 1) throw new Error(`Expected exactly one owned page; found ${pages.length}`);
const socket = new WebSocket(pages[0].webSocketDebuggerUrl);
await new Promise((resolve, reject) => {
  socket.addEventListener('open', resolve, { once: true });
  socket.addEventListener('error', reject, { once: true });
});
let nextId = 0;
const pending = new Map();
socket.addEventListener('message', event => {
  const message = JSON.parse(event.data);
  const callbacks = pending.get(message.id);
  if (!callbacks) return;
  pending.delete(message.id);
  message.error ? callbacks.reject(new Error(JSON.stringify(message.error))) : callbacks.resolve(message.result);
});
const call = (method, params) => new Promise((resolve, reject) => {
  const id = ++nextId;
  pending.set(id, { resolve, reject });
  socket.send(JSON.stringify({ id, method, params }));
});
const timeout = setTimeout(() => { console.error('Local validation timed out'); process.exit(1); }, 45000);
try {
  const response = await call('Runtime.evaluate', {
    expression: fs.readFileSync(expressionFile, 'utf8'),
    returnByValue: true,
    awaitPromise: true,
  });
  if (response.exceptionDetails) throw new Error(JSON.stringify(response.exceptionDetails));
  console.log(JSON.stringify(response.result.value, null, 2));
  if (screenshotPath) {
    const screenshot = await call('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(screenshotPath, Buffer.from(screenshot.data, 'base64'));
  }
} finally {
  clearTimeout(timeout);
  socket.close();
}
