// akun/components/BannerKartu0045.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKartu0045(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("akun.footer.label"));
  lines.push(t('akun.banner.caption'));
  lines.push(t("akun.header.title"));
  lines.push(t('akun.summary.notice'));
  lines.push(t('akun.detail.caption'));
  lines.push(t('akun.footer.notice'));
  lines.push(
    tp(
      "akun.count.vouchers",
      items.length,
    ),
  );
  return lines;
}

