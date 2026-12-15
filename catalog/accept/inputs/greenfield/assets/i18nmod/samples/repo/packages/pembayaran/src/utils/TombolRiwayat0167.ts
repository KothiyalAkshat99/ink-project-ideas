// pembayaran/utils/TombolRiwayat0167.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRiwayat0167(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pembayaran.banner.note') untuk teks");
  lines.push("pakai t('pembayaran.empty.label') untuk teks");
  lines.push(t('pembayaran.list.label'));
  lines.push(t('pembayaran.footer.label'));
  // TODO: t('pembayaran.summary.note') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.dialog.notice"));
  return lines;
}

