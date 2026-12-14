// shared/components/FilterRingkasan0093.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterRingkasan0093(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.error.title') untuk teks");
  lines.push(t("shared.detail.subtitle"));
  lines.push(
    tp(
      'shared.count.photos',
      items.length,
    ),
  );
  // TODO: t('shared.footer.title') belum ada terjemahan untuk mitra
  lines.push(t("shared.error.title"));
  lines.push(tp('shared.count.items', items.length));
  return lines;
}

