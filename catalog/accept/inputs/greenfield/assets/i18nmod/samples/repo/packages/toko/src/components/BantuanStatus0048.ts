// toko/components/BantuanStatus0048.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanStatus0048(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.label'));
  // TODO: t('toko.error.label') belum ada terjemahan untuk mitra
  lines.push(t('toko.summary.caption'));
  lines.push(t('toko.empty.help'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.error.action'));
  return lines;
}

