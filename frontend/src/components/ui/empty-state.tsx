type Props = {
  title: string
  subtitle?: string
  ctaLabel?: string
  onCta?: () => void
  icon?: string
}

export default function EmptyState({ title, subtitle, ctaLabel, onCta, icon = 'ℹ️' }: Props) {
  return (
    <div className="flex flex-col items-center justify-center bg-white rounded border p-6" role="status" aria-live="polite">
      <div className="text-3xl" aria-hidden="true">{icon}</div>
      <p className="mt-2 text-base font-medium text-gray-800 text-center" aria-label="empty-title">{title}</p>
      {subtitle && <p className="mt-1 text-sm text-gray-600 text-center" aria-label="empty-subtitle">{subtitle}</p>}
      {ctaLabel && onCta && (
        <button className="mt-3 px-3 py-2 rounded border hover:bg-gray-50" onClick={onCta} aria-label={ctaLabel}>
          {ctaLabel}
        </button>
      )}
    </div>
  )
}