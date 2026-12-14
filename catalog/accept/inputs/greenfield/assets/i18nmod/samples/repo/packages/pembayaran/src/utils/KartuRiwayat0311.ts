// pembayaran/utils/KartuRiwayat0311.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuRiwayat0311(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.error.action', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.form.action"));
  lines.push(t('pembayaran.list.action'));
  lines.push("pakai t('pembayaran.list.label') untuk teks");
  lines.push(t("pembayaran.form.label"));
  return lines;
}

