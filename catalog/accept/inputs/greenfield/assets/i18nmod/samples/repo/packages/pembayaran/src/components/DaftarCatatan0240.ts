// pembayaran/components/DaftarCatatan0240.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarCatatan0240(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("pembayaran.banner.cta", { amount: fmtRp(total) }));
  // TODO: t('pembayaran.empty.help') belum ada terjemahan untuk mitra
  return lines;
}

