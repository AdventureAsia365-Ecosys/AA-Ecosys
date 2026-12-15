// The one way tools/uat starts Chromium (AA-1425, S313 lesson 334): always with --disable-gpu. Chromium's GPU process on
// WSL shares the Windows GPU driver with any other GPU work of the machine; a headless test next to a GPU video encode
// crashed Windows (bug check 0x10E, S311) and took every running process with it. Headless pages render the same on
// the CPU. UAT_GPU=1 keeps the GPU for one run. tests/launch-args.test.cjs refuses a direct chromium.launch().
//   const { launch } = require('./lib/launch.cjs');   const browser = await launch(chromium, { headless: true });
'use strict';

function launchOptions(options = {}, env = process.env) {
  const args = [...(options.args || [])];
  if (env.UAT_GPU !== '1' && !args.includes('--disable-gpu')) args.push('--disable-gpu');
  return { ...options, args };
}

function launch(chromium, options = {}) {
  return chromium.launch(launchOptions(options));
}

module.exports = { launch, launchOptions };
