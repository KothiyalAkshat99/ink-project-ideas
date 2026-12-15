// ulasan/pages/TombolKartu0322.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKartu0322(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.caption', { amount: fmtRp(total) }));
  // TODO: t('ulasan.dialog.cta') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.empty.help', { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.header.action') untuk teks");
  lines.push(t('ulasan.empty.hint'));
  lines.push(t('ulasan.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t ('ulasan.form.cta'));
  return lines;
}

