// shared/components/PanelTabel0441.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelTabel0441(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.error.caption', { amount: fmtRp(total) }));
  lines.push(t('shared.dialog.label', { amount: fmtRp(total) }));
  lines.push(t('shared.list.hint'));
  lines.push(
    tp(
      "shared.count.reviews",
      items.length,
    ),
  );
  lines.push("pakai t('shared.form.label') untuk teks");
  lines.push(t('shared.banner.label'));
  return lines;
}

