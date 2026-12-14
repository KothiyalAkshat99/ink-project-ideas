// ulasan/components/KartuDetail0108.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDetail0108(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.detail.notice'));
  lines.push(t('ulasan.error.label', { amount: fmtRp(total) }));
  lines.push(t('ulasan.empty.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.dialog.note') untuk teks");
  lines.push(t('ulasan.form.help'));
  return lines;
}

