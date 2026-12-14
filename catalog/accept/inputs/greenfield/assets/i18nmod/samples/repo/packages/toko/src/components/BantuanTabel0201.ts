// toko/components/BantuanTabel0201.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanTabel0201(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.header.hint'));
  lines.push(t('toko.summary.notice', { amount: fmtRp(total) }));
  // TODO: t('toko.detail.notice') belum ada terjemahan untuk mitra
  // TODO: t('toko.banner.title') belum ada terjemahan untuk mitra
  lines.push(t('toko.error.subtitle', { amount: fmtRp(total) }));
  return lines;
}

