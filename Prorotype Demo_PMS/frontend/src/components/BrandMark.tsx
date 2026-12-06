import type { CSSProperties } from 'react'
import mark from '@/assets/brand/pms-logo-mark.png'

const MASK: CSSProperties = {
  maskImage: `url(${mark})`, maskSize: 'contain', maskRepeat: 'no-repeat', maskPosition: 'center',
  WebkitMaskImage: `url(${mark})`, WebkitMaskSize: 'contain', WebkitMaskRepeat: 'no-repeat', WebkitMaskPosition: 'center',
}

/** The PMS logo (CR-034, decision 0036 B14): the cut-out logo used as a mask, painted with the main colour of the system
 *  (`bg-primary`, so it follows the theme and stays sharp at any size). At the top of the menu and on the login page;
 *  the favicon is the black version cut square with round corners (index.html). `className` gives the size. */
export default function BrandMark({ className = 'size-9' }: { className?: string }) {
  return <span role="img" aria-label="PMS" className={`block shrink-0 bg-primary ${className}`} style={MASK} />
}
