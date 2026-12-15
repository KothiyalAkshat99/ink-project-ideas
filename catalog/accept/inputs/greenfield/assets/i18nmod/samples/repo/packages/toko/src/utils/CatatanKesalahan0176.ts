// toko/utils/CatatanKesalahan0176.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKesalahan0176(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('toko.form.notice'));
  lines.push(tracker.t('klik'));
  // TODO: t('toko.detail.help') belum ada terjemahan untuk mitra
  lines.push(t('toko.footer.action'));
  // TODO: t('toko.detail.help') belum ada terjemahan untuk mitra
  return lines;
}

