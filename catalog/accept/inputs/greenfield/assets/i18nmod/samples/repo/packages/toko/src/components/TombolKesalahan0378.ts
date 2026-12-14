// toko/components/TombolKesalahan0378.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKesalahan0378(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.list.help'));
  lines.push(t ('toko.footer.notice'));
  lines.push(t('toko.empty.subtitle'));
  lines.push(t('toko.error.label'));
  // TODO: t('toko.summary.help') belum ada terjemahan untuk mitra
  return lines;
}

