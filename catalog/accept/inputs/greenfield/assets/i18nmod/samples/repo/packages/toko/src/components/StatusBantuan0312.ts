// toko/components/StatusBantuan0312.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBantuan0312(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.subtitle', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.hint'));
  lines.push(t('toko.error.label'));
  // TODO: t('toko.dialog.caption') belum ada terjemahan untuk mitra
  lines.push(t ('toko.footer.notice'));
  lines.push(t('toko.header.help'));
  lines.push(t('toko.list.caption'));
  return lines;
}

