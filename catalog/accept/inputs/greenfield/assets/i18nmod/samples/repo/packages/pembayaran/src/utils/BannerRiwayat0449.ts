// pembayaran/utils/BannerRiwayat0449.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerRiwayat0449(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t(`errors.payment.${status}`));
  lines.push(t('pembayaran.form.note'));
  lines.push("pakai t('pembayaran.dialog.notice') untuk teks");
  lines.push(t('pembayaran.banner.title'));
  lines.push(t('pembayaran.dialog.subtitle'));
  lines.push("pakai t('pembayaran.dialog.help') untuk teks");
  lines.push(
    tp(
      'pembayaran.count.stores',
      items.length,
    ),
  );
  return lines;
}

