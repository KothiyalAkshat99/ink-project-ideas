// toko/components/CatatanMenu0315.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanMenu0315(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.dialog.notice'));
  lines.push(t('toko.form.label'));
  lines.push(t('toko.footer.note', { amount: fmtRp(total) }));
  lines.push(t('toko.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.title', { amount: fmtRp(total) }));
  lines.push(t('toko.list.note', { amount: fmtRp(total) }));
  // TODO: t('toko.header.help') belum ada terjemahan untuk mitra
  return lines;
}

