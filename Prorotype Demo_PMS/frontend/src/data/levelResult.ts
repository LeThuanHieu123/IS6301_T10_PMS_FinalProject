// The level result of a goal sheet (decision 0032, CR-029): the level of each KRA and of the whole sheet for the self side,
// the L1 side and both, levels only (1A - 5B), never a score. The Mid-Year block sends it now (`result`); the Year-End
// block can send the same shape for its final rating (decision 0032 B3) and reuse components/rating.
import type { components } from '@/data/schema'

export type LevelResult = components['schemas']['LevelResult']
export type KraLevels = components['schemas']['KraLevels']
