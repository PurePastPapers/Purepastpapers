import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

// Let the OS reserve an ephemeral port. Random low ports can collide or be
// browser-restricted (the old ink fixture occasionally selected IRC port 6665).
export async function startTestServer() {
  const server = spawn(process.execPath, [
    fileURLToPath(new URL('../../tools/serve.mjs', import.meta.url)), '0',
  ], { stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, PORT: '0' } });
  let output = '';
  try {
    const port = await new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error(`Test server did not become ready: ${output}`)), 10_000);
      const finish = (error, value) => {
        clearTimeout(timer);
        server.stdout.off('data', onData);
        server.off('error', onError);
        server.off('exit', onExit);
        error ? reject(error) : resolve(value);
      };
      const onData = chunk => {
        output += chunk;
        const match = output.match(/Open http:\/\/localhost:(\d+)/);
        if (match) finish(null, Number(match[1]));
      };
      const onError = error => finish(error);
      const onExit = code => finish(new Error(`Test server exited (${code}): ${output}`));
      server.stdout.on('data', onData);
      server.stderr.on('data', chunk => { output += chunk; });
      server.once('error', onError);
      server.once('exit', onExit);
    });
    return { server, base: `http://127.0.0.1:${port}` };
  } catch (error) {
    server.kill();
    throw error;
  }
}
