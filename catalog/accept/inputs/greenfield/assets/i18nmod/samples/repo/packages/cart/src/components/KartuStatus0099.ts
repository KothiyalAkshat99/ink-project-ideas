// cart/components/KartuStatus0099.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuStatus0099(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('cart.dialog.notice') untuk teks");
  lines.push(t('cart.empty.notice'));
  // TODO: t('cart.error.help') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('cart.detail.cta'));
  lines.push(t('cart.header.label', { amount: fmtRp(total) }));
  lines.push(t('cart.list.help'));
  return lines;
}

