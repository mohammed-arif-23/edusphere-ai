import { nanoid } from 'nanoid';
import { mutateDocument, type AppDocument } from '@/lib/document-store';
import type { Stage, AppScene } from '@/lib/types/stage';
import { putAsset } from '@/lib/media/asset-pool';

export async function openBinarySearchDemo(): Promise<string> {
  const response = await fetch('/edusphere/binary-search.json');
  if (!response.ok) throw new Error('Could not load the binary search lesson.');
  const source = (await response.json()) as { stage: Stage; scenes: AppScene[] };
  const id = nanoid();
  const now = Date.now();
  const scenes = await Promise.all(
    source.scenes.map(async (scene) => ({
      ...scene,
      id: `${id}-${scene.id}`,
      stageId: id,
      createdAt: now,
      updatedAt: now,
      actions: await Promise.all(
        (scene.actions ?? []).map(async (action) => {
          if (action.type !== 'speech' || !action.audioId) return action;
          const audio = await fetch(action.audioId);
          if (!audio.ok) throw new Error('Could not load the demo narration.');
          const audioId = await putAsset(await audio.blob(), { contentType: 'audio/mpeg' });
          return { ...action, audioId };
        }),
      ),
    })),
  );
  const document: AppDocument = {
    stage: { ...source.stage, id, createdAt: now, updatedAt: now },
    scenes,
    outline: { outlines: [], generationComplete: true, createdAt: now, updatedAt: now },
  };
  await mutateDocument(
    id,
    async (_unread, store) => {
      await store.saveDocument(document);
    },
    {},
    { mode: 'replace' },
  );
  return id;
}
