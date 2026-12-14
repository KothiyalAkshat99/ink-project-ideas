// pembayaran/components/BannerInfo0138.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerInfo0138(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.form.note'));
  lines.push(t('pembayaran.banner.title', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.footer.help') belum ada terjemahan untuk mitra
  // TODO: t('pembayaran.empty.hint') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'pembayaran.count.stores',
      items.length,
    ),
  );
  lines.push(t('pembayaran.detail.cta'));
  return lines;
}

