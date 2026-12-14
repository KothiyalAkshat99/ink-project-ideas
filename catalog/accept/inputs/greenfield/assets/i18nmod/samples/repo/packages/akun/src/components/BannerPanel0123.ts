// akun/components/BannerPanel0123.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerPanel0123(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.dialog.hint') untuk teks");
  lines.push("pakai t('akun.error.caption') untuk teks");
  lines.push("pakai t('akun.footer.caption') untuk teks");
  lines.push(t('akun.list.action', { amount: fmtRp(total) }));
  lines.push(t("akun.banner.note", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'akun.count.photos',
      items.length,
    ),
  );
  return lines;
}

