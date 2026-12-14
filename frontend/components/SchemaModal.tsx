'use client'

import { X } from 'lucide-react'
import { Button } from '@/components/ui/button'

interface Props {
  schema: string
  isOpen: boolean
  onClose: () => void
}

export default function SchemaModal({ schema, isOpen, onClose }: Props) {
  if (!isOpen) return null

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 px-4 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
      aria-labelledby="schema-modal-title"
      onClick={onClose}
    >
      <div
        className="flex max-h-[85vh] w-full max-w-3xl flex-col overflow-hidden rounded-lg border bg-card shadow-xl"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="flex items-center justify-between border-b px-5 py-3">
          <div>
            <h2 id="schema-modal-title" className="text-sm font-semibold">
              Schema
            </h2>
            <p className="text-xs text-muted-foreground">
              Uploaded database structure
            </p>
          </div>
          <Button
            type="button"
            variant="ghost"
            size="icon"
            onClick={onClose}
            aria-label="Close schema modal"
            className="h-8 w-8"
          >
            <X className="h-4 w-4" />
          </Button>
        </div>

        <div className="min-h-0 overflow-auto p-5">
          <pre className="whitespace-pre-wrap rounded-md border bg-muted/30 p-4 font-mono text-xs leading-relaxed text-foreground">
            {schema}
          </pre>
        </div>
      </div>
    </div>
  )
}
