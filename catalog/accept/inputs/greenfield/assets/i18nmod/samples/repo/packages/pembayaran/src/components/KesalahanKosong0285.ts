// pembayaran/components/KesalahanKosong0285.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKosong0285(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pembayaran.error.title') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.detail.action'));
  lines.push(t('pembayaran.footer.help'));
  return lines;
}

