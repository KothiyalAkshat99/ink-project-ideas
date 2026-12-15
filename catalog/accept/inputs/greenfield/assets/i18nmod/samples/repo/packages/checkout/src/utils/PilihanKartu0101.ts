// checkout/utils/PilihanKartu0101.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKartu0101(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.form.action', { amount: fmtRp(total) }));
  lines.push(t('checkout.list.label', { amount: fmtRp(total) }));
  lines.push("pakai t('checkout.header.subtitle') untuk teks");
  lines.push("pakai t('checkout.summary.note') untuk teks");
  // TODO: t('checkout.form.caption') belum ada terjemahan untuk mitra
  lines.push(t('checkout.header.notice'));
  lines.push(t('checkout.header.notice'));
  return lines;
}

