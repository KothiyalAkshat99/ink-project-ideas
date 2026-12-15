// pembayaran/utils/KosongDetail0134.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDetail0134(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pembayaran.banner.note') untuk teks");
  lines.push(t('pembayaran.banner.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t("pembayaran.summary.label"));
  return lines;
}

