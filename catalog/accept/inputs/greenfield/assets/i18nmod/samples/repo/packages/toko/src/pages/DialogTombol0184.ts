// toko/pages/DialogTombol0184.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogTombol0184(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.form.notice', { amount: fmtRp(total) }));
  lines.push(t('toko.list.hint'));
  // TODO: t('toko.form.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('toko.detail.note', { amount: fmtRp(total) }));
  lines.push(t("toko.banner.title"));
  // TODO: t('toko.form.action') belum ada terjemahan untuk mitra
  lines.push(t ('toko.dialog.title'));
  return lines;
}

