// toko/pages/RiwayatKartu0100.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKartu0100(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.summary.notice'));
  lines.push(t('toko.empty.hint'));
  lines.push(t('toko.list.help'));
  lines.push(t ('toko.banner.help'));
  lines.push(t('toko.footer.note'));
  lines.push(t('toko.detail.help'));
  return lines;
}

