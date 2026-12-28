// Runs the scripts in Python outside of the page, so the page never freezes. gen.mjs copies this file next to them.
import { loadPyodide } from './pyodide/pyodide.mjs';

const start = async () => {
  const scripts = fetch(new URL('scripts.zip', import.meta.url)).then((answer) => {
    if (!answer.ok) throw new Error(`scripts.zip: ${answer.status}`);
    return answer.arrayBuffer();
  });
  const [python, archive] = await Promise.all([loadPyodide().then((loaded) => { postMessage({ stage: 'dictionary' }); return loaded; }), scripts]);
  python.unpackArchive(archive, 'zip', { extractDir: '/scripts' });
  return python.runPython('import sys\nsys.path.insert(0, "/scripts")\nfrom validation.catalog.live import run\nrun');
};
const ready = start();
onmessage = async ({ data: { key, id, text, file } }) => {
  try {
    const run = await ready;
    postMessage({ key, ...JSON.parse(run(id, text, file)) });
  } catch (error) {
    console.error(error);
    postMessage({ key, failed: true });
  }
};
