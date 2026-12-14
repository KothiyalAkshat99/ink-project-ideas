// pencarian/utils/KesalahanDaftar0365.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDaftar0365(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.caption'));
  lines.push(t("pencarian.form.subtitle"));
  lines.push(t('pencarian.header.help'));
  lines.push(t('pencarian.detail.notice'));
  lines.push(t('pencarian.header.hint'));
  lines.push(tp("pencarian.count.items", items.length));
  return lines;
}

