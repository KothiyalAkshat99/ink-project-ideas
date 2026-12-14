// toko/components/RiwayatPanel0180.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatPanel0180(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.footer.note'));
  lines.push(t('toko.form.help'));
  // TODO: t('toko.banner.action') belum ada terjemahan untuk mitra
  return lines;
}

