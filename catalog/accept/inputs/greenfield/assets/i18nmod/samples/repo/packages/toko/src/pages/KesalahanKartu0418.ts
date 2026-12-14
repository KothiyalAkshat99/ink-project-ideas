// toko/pages/KesalahanKartu0418.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKartu0418(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.dialog.note'));
  lines.push(t('toko.list.subtitle', { amount: fmtRp(total) }));
  lines.push(t("toko.list.label", { amount: fmtRp(total) }));
  lines.push(t ('toko.form.cta'));
  lines.push(t('toko.header.label'));
  lines.push(t('toko.dialog.help'));
  // TODO: t('toko.header.hint') belum ada terjemahan untuk mitra
  return lines;
}

