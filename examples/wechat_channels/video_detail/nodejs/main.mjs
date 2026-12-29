/** Send one bounded wechat_channels video_detail request. */
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { run } from '../../../_shared/node_request.mjs';

export function main(args = process.argv.slice(2)) {
  return run('channels_detail', args);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exitCode = await main();
}
