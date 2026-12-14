// pembayaran/components/TombolKartu0291.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKartu0291(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.error.hint', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.banner.note'));
  lines.push("pakai t('pembayaran.banner.hint') untuk teks");
  lines.push(t("pembayaran.footer.note"));
  lines.push("pakai t('pembayaran.empty.help') untuk teks");
  lines.push("pakai t('pembayaran.form.action') untuk teks");
  lines.push(t('pembayaran.error.cta', { amount: fmtRp(total) }));
  return lines;
}

