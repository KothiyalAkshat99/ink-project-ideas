// pembayaran/components/PanelRingkasan0252.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelRingkasan0252(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pembayaran.empty.label') untuk teks");
  // TODO: t('pembayaran.list.cta') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.banner.cta', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.form.title"));
  return lines;
}

