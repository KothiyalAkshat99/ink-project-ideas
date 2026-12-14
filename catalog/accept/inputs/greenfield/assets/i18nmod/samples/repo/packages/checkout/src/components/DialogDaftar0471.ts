// checkout/components/DialogDaftar0471.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDaftar0471(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.detail.caption') untuk teks");
  lines.push(t('checkout.banner.title'));
  lines.push(t('checkout.dialog.subtitle'));
  lines.push(
    tp(
      'checkout.count.orders',
      items.length,
    ),
  );
  // TODO: t('checkout.detail.subtitle') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.dialog.notice'));
  return lines;
}

