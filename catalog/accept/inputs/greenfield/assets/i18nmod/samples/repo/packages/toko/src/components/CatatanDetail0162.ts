// toko/components/CatatanDetail0162.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDetail0162(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.footer.note'));
  lines.push(t("toko.header.action"));
  // TODO: t('toko.header.subtitle') belum ada terjemahan untuk mitra
  lines.push(tp("toko.count.reviews", items.length));
  lines.push(tracker.t('klik'));
  return lines;
}

