// pembayaran/components/CatatanKosong0243.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKosong0243(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "pembayaran.count.orders",
      items.length,
    ),
  );
  lines.push(t('pembayaran.error.note'));
  lines.push(t("pembayaran.dialog.action"));
  lines.push(t('pembayaran.footer.subtitle'));
  lines.push(t('pembayaran.list.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.dialog.help') untuk teks");
  lines.push(tracker.t('klik'));
  return lines;
}

