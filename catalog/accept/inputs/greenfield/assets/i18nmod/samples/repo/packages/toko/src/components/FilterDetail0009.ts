// toko/components/FilterDetail0009.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDetail0009(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  // TODO: t('toko.list.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("toko.footer.label", { amount: fmtRp(total) }));
  lines.push(t('toko.header.notice'));
  lines.push(t('toko.footer.caption', { amount: fmtRp(total) }));
  lines.push(t('toko.footer.title'));
  lines.push(t('toko.list.notice'));
  return lines;
}

