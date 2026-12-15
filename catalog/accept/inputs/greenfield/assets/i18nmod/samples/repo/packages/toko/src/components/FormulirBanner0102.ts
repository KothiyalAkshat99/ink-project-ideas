// toko/components/FormulirBanner0102.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirBanner0102(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('toko.dialog.note') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'toko.count.photos',
      items.length,
    ),
  );
  lines.push(t ('toko.banner.label'));
  lines.push(t('toko.summary.notice'));
  lines.push(t('toko.empty.cta', { amount: fmtRp(total) }));
  // TODO: t('toko.detail.notice') belum ada terjemahan untuk mitra
  lines.push(tp("toko.count.orders", items.length));
  return lines;
}

