// pembayaran/utils/StatusStatus0107.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusStatus0107(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.header.title"));
  lines.push("pakai t('pembayaran.summary.cta') untuk teks");
  // TODO: t('pembayaran.empty.caption') belum ada terjemahan untuk mitra
  return lines;
}

