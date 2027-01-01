import { linesOf } from '../lines.mjs';

// One empty line separates the parts of a document. A block of code keeps its lines as they are.
export default function check(page) {
  const lines = linesOf(page.text);
  if (!lines.at(-1).line) lines.pop(); // the last line ends with a line break, no empty line follows it
  const empty = (at) => at >= 0 && at < lines.length && !lines[at].code && !lines[at].line.trim();
  const remarks = lines.flatMap((_, at) => (empty(at) && empty(at - 1) && !empty(at - 2) ? [`строка ${at + 1}: повторная пустая строка`] : []));
  return { places: 1, remarks };
}
