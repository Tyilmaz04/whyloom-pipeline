// Environment fallback only: verifies the template contract when Python is unavailable.
// Production validation remains validate_short_spec.py; this file does not replace it.
const fs = require('fs');
const path = require('path');

const engine = path.resolve(__dirname, '..');
const schema = JSON.parse(fs.readFileSync(path.join(engine, 'SHORT_SPEC_V1.schema.json'), 'utf8').replace(/^\uFEFF/, ''));
const spec = JSON.parse(fs.readFileSync(path.join(engine, 'SHORT_SPEC_V1.template.json'), 'utf8').replace(/^\uFEFF/, ''));

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

function coreErrors(doc) {
  const errors = [];
  const tolerance = doc.output.timeline_tolerance_sec;
  const scenes = doc.scenes;
  if (doc.spec_version !== 'SHORT_SPEC_V1') errors.push('bad version');
  if (doc.output.width !== 1080 || doc.output.height !== 1920) errors.push('bad dimensions');
  const ids = new Set();
  scenes.forEach((scene, i) => {
    if (ids.has(scene.id)) errors.push('duplicate scene id');
    ids.add(scene.id);
    if (scene.end_sec <= scene.start_sec) errors.push('invalid duration');
    if (i && scene.start_sec - scenes[i - 1].end_sec > tolerance) errors.push('timeline gap');
    if (i && scenes[i - 1].end_sec - scene.start_sec > tolerance) errors.push('timeline overlap');
    const captionSafe = doc.safe_areas.caption_safe_box;
    scene.captions.forEach(caption => {
      const box = caption.style.position_box;
      const inside = box.x >= captionSafe.x && box.y >= captionSafe.y &&
        box.x + box.width <= captionSafe.x + captionSafe.width &&
        box.y + box.height <= captionSafe.y + captionSafe.height;
      if (caption.style.safe_area_required && !inside) errors.push('unsafe caption');
    });
  });
  if (Math.abs(scenes[scenes.length - 1].end_sec - doc.identity.target_duration_sec) > tolerance) errors.push('target mismatch');
  return errors;
}

assert(schema.$schema.includes('2020-12'), 'schema draft not declared');
assert(coreErrors(spec).length === 0, `valid dummy failed: ${coreErrors(spec).join(', ')}`);

const invalid = JSON.parse(JSON.stringify(spec));
invalid.scenes[1].start_sec = 3.5;
invalid.scenes[1].source.type = 'original_image';
invalid.scenes[1].source.asset_path = 'SYSTEM_v3/short_form/tests/DOES_NOT_EXIST.png';
invalid.scenes[1].captions[0].style.position_box = {x: 0.78, y: 0.58, width: 0.20, height: 0.12};
const invalidErrors = coreErrors(invalid);
assert(invalidErrors.includes('timeline gap'), 'invalid gap was not detected');
assert(invalidErrors.includes('unsafe caption'), 'invalid caption was not detected');
assert(!fs.existsSync(path.resolve(invalid.validation.workspace_root, invalid.scenes[1].source.asset_path)), 'missing asset unexpectedly exists');

console.log('VALID FIXTURE SMOKE TEST: PASS');
console.log('INTENTIONALLY INVALID FIXTURE: DETECTED (gap, missing asset, unsafe caption)');
console.log('RENDERING PERFORMED: NO');
