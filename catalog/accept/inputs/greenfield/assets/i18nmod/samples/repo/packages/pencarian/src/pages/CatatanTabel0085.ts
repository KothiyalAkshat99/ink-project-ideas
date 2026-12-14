// pencarian/pages/CatatanTabel0085.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanTabel0085(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t(`order.status.${status}`));
  lines.push(t('pencarian.form.label', { amount: fmtRp(total) }));
  lines.push(t('pencarian.error.note'));
  lines.push(tp('pencarian.count.reviews', items.length));
  lines.push("pakai t('pencarian.header.help') untuk teks");
  return lines;
}

