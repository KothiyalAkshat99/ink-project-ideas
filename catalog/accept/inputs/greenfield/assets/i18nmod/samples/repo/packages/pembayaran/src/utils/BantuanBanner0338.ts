// pembayaran/utils/BantuanBanner0338.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanBanner0338(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.form.help') belum ada terjemahan untuk mitra
  lines.push(t('shipping.courier.' + status));
  lines.push(t('pembayaran.list.title'));
  lines.push("pakai t('pembayaran.dialog.cta') untuk teks");
  lines.push(t('pembayaran.list.subtitle'));
  return lines;
}

