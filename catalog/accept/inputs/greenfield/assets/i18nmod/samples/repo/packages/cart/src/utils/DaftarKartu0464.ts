// cart/utils/DaftarKartu0464.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKartu0464(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('cart.footer.action'));
  lines.push(t('cart.header.note'));
  // TODO: t('cart.form.help') belum ada terjemahan untuk mitra
  lines.push(t('cart.dialog.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.header.title'));
  return lines;
}

