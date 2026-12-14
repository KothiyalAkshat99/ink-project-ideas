// toko/components/RingkasanPilihan0465.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanPilihan0465(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.summary.action', { amount: fmtRp(total) }));
  lines.push(t('toko.dialog.note'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.banner.subtitle'));
  lines.push(t('toko.empty.help', { amount: fmtRp(total) }));
  lines.push(t('toko.footer.label'));
  return lines;
}

