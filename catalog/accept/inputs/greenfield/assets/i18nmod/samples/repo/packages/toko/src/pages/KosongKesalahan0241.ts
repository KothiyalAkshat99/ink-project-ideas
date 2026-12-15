// toko/pages/KosongKesalahan0241.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKesalahan0241(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.footer.subtitle'));
  lines.push(t('toko.header.action'));
  lines.push("pakai t('toko.summary.help') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('toko.dialog.subtitle', { amount: fmtRp(total) }));
  return lines;
}

