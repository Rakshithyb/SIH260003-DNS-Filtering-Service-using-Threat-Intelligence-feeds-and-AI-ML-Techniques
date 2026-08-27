import { ConstellationField as ConstellationFieldRenderer } from './threeui-shaders/neuform-isolated/NeuformBatchEffects';

export default function ConstellationField() {
  return (
    <ConstellationFieldRenderer
      variant="constellation-field"
      mode="dark"
      className="absolute inset-0 z-0 opacity-20"
      style={{ background: '#000000' }}
      speed={2.5}
    />
  );
}
