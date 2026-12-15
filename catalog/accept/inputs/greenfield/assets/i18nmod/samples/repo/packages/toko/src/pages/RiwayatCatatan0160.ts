// toko/pages/RiwayatCatatan0160.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatCatatan0160(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.subtitle'));
  // TODO: t('toko.footer.notice') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'toko.count.photos',
      items.length,
    ),
  );
  lines.push(t('toko.list.note'));
  return lines;
}

