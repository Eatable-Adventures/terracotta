import icons from '@/generated/icons.json'
import { cn } from '@/lib/utils'
const points = icons.points as Record<string, string>
/** Material Symbols Outlined, weight 300. Decorative unless a label is given. */
export function Icon({ name, size = 20, className, label }: { name: string; size?: number; className?: string; label?: string }) {
  return (
    <span className={cn('icon', className)} style={{ fontSize: size }} role={label ? 'img' : undefined} aria-label={label} aria-hidden={label ? undefined : true}>
      {points[name] ? String.fromCodePoint(parseInt(points[name], 16)) : ''}
    </span>
  )
}
