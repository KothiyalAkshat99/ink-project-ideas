// toko/components/RingkasanTabel0384.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTabel0384(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'toko.count.orders',
      items.length,
    ),
  );
  lines.push(t("toko.banner.caption"));
  lines.push(t('toko.detail.caption'));
  // TODO: t('toko.header.hint') belum ada terjemahan untuk mitra
  lines.push(t('toko.list.note'));
  lines.push(t('toko.empty.label'));
  return lines;
}

