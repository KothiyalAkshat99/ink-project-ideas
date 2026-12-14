// pencarian/components/BannerRiwayat0483.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerRiwayat0483(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.summary.action", { amount: fmtRp(total) }));
  lines.push(t('pencarian.dialog.cta'));
  lines.push(
    tp(
      'pencarian.count.stores',
      items.length,
    ),
  );
  lines.push(tp("pencarian.count.vouchers", items.length));
  // TODO: t('pencarian.dialog.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

