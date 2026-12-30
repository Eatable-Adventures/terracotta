import type { ReactNode } from 'react'
import type { Rule } from '@/components/docs/blocks'
export type Spec = {
  name: string; summary: string
  /** the specimen in preview/ that this page documents */
  specimen: string
  /** file in src/components/ui that builds it here */
  file: string
  /** shadcn components to install in an app */
  shadcn: string
  Demo: () => ReactNode
  when: string[]; whenNot: string[]
  variants?: { name: string; node: ReactNode; use: string }[]
  anatomy: [string, string][]
  rules: Rule[]
  content?: string[]
  behaviour: string[]
  states?: ReactNode
  style: [string, string, string][]
  code: string
  keys: [string, string][]
  a11y: string[]
  related: string[]
}
