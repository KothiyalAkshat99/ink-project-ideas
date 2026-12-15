// pembayaran/utils/TombolKesalahan0293.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKesalahan0293(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.footer.notice'));
  lines.push(t('pembayaran.detail.help', { amount: fmtRp(total) }));
  return lines;
}

