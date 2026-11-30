// The five reactions of a comment (BR-16.6, decision 0027 B8), in the order they are offered: no Haha, no Phẫn nộ.
import type { ReactionKind } from '@/data/midyear'

export const REACTIONS: { key: ReactionKind; label: string; icon: string }[] = [
  { key: 'like', label: 'Thích', icon: '👍' },
  { key: 'love', label: 'Yêu thích', icon: '❤️' },
  { key: 'clap', label: 'Hoan hô', icon: '👏' },
  { key: 'wow', label: 'Wow', icon: '😮' },
  { key: 'sad', label: 'Buồn', icon: '😢' },
]

export const REACTION_BY_KEY = Object.fromEntries(REACTIONS.map((r) => [r.key, r])) as Record<ReactionKind, (typeof REACTIONS)[number]>
