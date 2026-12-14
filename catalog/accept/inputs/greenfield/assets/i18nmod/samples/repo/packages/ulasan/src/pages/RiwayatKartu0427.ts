// ulasan/pages/RiwayatKartu0427.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKartu0427(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.help'));
  lines.push(t("ulasan.error.hint"));
  lines.push(t('ulasan.detail.action'));
  lines.push(t ('ulasan.list.hint'));
  lines.push(t('ulasan.detail.cta'));
  lines.push(tp('ulasan.count.vouchers', items.length));
  // TODO: t('ulasan.header.title') belum ada terjemahan untuk mitra
  return lines;
}

