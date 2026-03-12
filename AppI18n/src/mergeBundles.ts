export type JsonRecord = Record<string, unknown>;

const isRecord = (value: unknown): value is JsonRecord => (
  typeof value === 'object' && value !== null && !Array.isArray(value)
);

export function mergeTranslationBundles(...bundles: JsonRecord[]): JsonRecord {
  const merged: JsonRecord = {};

  const deepMerge = (target: JsonRecord, source: JsonRecord): JsonRecord => {
    const next: JsonRecord = { ...target };
    Object.entries(source).forEach(([key, value]) => {
      const existing = next[key];
      if (isRecord(existing) && isRecord(value)) {
        next[key] = deepMerge(existing, value);
        return;
      }
      next[key] = value;
    });
    return next;
  };

  bundles.forEach((bundle) => {
    Object.assign(merged, deepMerge(merged, bundle));
  });

  return merged;
}
