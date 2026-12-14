// toko/components/MenuBantuan0066.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuBantuan0066(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.footer.title', { amount: fmtRp(total) }));
  // TODO: t('toko.error.help') belum ada terjemahan untuk mitra
  lines.push(tp('toko.count.reviews', items.length));
  lines.push(t('toko.header.notice'));
  lines.push(tp("toko.count.stores", items.length));
  return lines;
}

