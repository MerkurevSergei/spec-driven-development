// Runs the scripts in Python outside of the page, so the page never freezes. gen.mjs copies this file next to them.
import { loadPyodide } from './pyodide/pyodide.mjs';

const load = async (file) => {
  const answer = await fetch(new URL(file, import.meta.url));
  if (!answer.ok) throw new Error(`${file}: ${answer.status}`);
  return answer.arrayBuffer();
};
const start = async () => {
  const [python, scripts] = await Promise.all([loadPyodide(), load('scripts.zip')]);
  python.unpackArchive(scripts, 'zip', { extractDir: '/scripts' });
  return [python, python.runPython('import sys\nsys.path.insert(0, "/scripts")\nfrom validation.catalog.live import run\nrun')];
};
const ready = start();
let dictionary;
const addDictionary = async (python) => {
  postMessage({ stage: 'dictionary' });
  python.unpackArchive(await load('dictionary.zip'), 'zip', { extractDir: '/scripts' });
  python.runPython('import importlib\nimportlib.invalidate_caches()');
};
onmessage = async ({ data: { key, id, text, file } }) => {
  try {
    const [python, run] = await ready;
    let answer;
    try {
      answer = run(id, text, file);
    } catch (error) {
      // the dictionary is the largest file, and many rules never open it
      if (error.type !== 'ModuleNotFoundError') throw error;
      await (dictionary ??= addDictionary(python));
      answer = run(id, text, file);
    }
    postMessage({ key, ...JSON.parse(answer) });
  } catch (error) {
    console.error(error);
    postMessage({ key, failed: true });
  }
};
