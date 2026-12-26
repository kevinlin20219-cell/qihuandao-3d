// 第二章的背景音乐：六首，按剧情换。播放、风声、鸟叫、开关都在 ch1_audio.ts 的 ChapterTune 里；曲子由 tools/audio/ch2/ 生成。
import { ChapterTune } from './ch1_audio';
import type { Ch2Play } from './chapter2_play';

export const makeCh2Audio = (P: Ch2Play, sceneReady: () => boolean) => new ChapterTune({
  base: 'audio/ch2/', next: { trail: 'rescue', rescue: 'craft', craft: 'rapids', rapids: 'turtle', turtle: 'finale' },
  wind: { trail: 0.02, rescue: 0.03, craft: 0.015, rapids: 0.05, turtle: 0.015, finale: 0.01 }, birds: { trail: 1.2, rescue: 0.7, craft: 1.2, rapids: 0.1, turtle: 0.8, finale: 1.4 },
  want: () => ({ tracks: 'trail', spotted: 'rescue', reunited: 'craft', raft: 'rapids', turtle: 'turtle', done: 'finale' } as Record<string, string>)[P.s.stage] ?? 'trail',
  busy: () => P.g.ui.busy(), ready: sceneReady,
});
