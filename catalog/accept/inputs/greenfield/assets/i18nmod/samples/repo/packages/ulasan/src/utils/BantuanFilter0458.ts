// ulasan/utils/BantuanFilter0458.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanFilter0458(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.subtitle'));
  lines.push(t('ulasan.error.subtitle'));
  lines.push(t ('ulasan.header.action'));
  lines.push(t('ulasan.detail.help'));
  // TODO: t('ulasan.dialog.action') belum ada terjemahan untuk mitra
  return lines;
}

