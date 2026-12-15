// pembayaran/components/TabelFormulir0381.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelFormulir0381(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.footer.help', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.banner.hint') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  return lines;
}

