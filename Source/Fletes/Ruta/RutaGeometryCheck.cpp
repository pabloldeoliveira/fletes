#include "RutaDriveCheck.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "RutaGame.h"
#include "RutaGeometryCamera.h"
#include "RutaMover.h"
#include "RutaPortal.h"
#include "RutaTunnel.h"
#include "Engine/World.h"
#include "Containers/Ticker.h"
#include "Misc/AutomationTest.h"

namespace
{
	/** @brief Ensaya un recorrido por el centro de la galería sin mover la cámara de comparación.
	 * @param State Estado real de la partida.
	 * @param In Boca de entrada.
	 * @param Out Boca de salida.
	 * @return Verdadero si se conserva el modo al entrar y se activa el destino al salir.
	 */
	bool Cross(URutaGeometry& State, const URutaPortal& In, const URutaPortal& Out)
	{
		const ERutaGeometry Before = State.Current();
		const auto Expected = (&In == &Out || !Out.bChangeOnExit) ? Before : Out.Destination;
		State.ForgetPath();
		State.Observe(In.GetComponentLocation() + In.GetForwardVector() * 125);
		State.Observe(In.GetComponentLocation() - In.GetForwardVector() * 125);

		if (!State.InPassage() || State.Current() != Before)
		{
			return false;
		}

		const FVector Junction = In.GetOwner()->GetActorLocation() + FVector(0, 0, 95);
		const auto Walk = [&](FVector A, FVector B)
		{
			const int32 N = FMath::Max(1, FMath::CeilToInt(FVector::Dist(A, B) / 500));

			for (int32 I = 1; I <= N; ++I)
			{
				State.Observe(FMath::Lerp(A, B, double(I) / N));
			}

		};
		Walk(In.GetComponentLocation() - In.GetForwardVector() * 125, Junction);
		Walk(Junction, Out.GetComponentLocation() - Out.GetForwardVector() * 125);

		if (!State.InPassage() || State.Current() != Before)
		{
			return false;
		}

		State.Observe(Out.GetComponentLocation() + Out.GetForwardVector() * 125);
		const bool bPassed = !State.InPassage() && State.Current() == Expected;
		State.ForgetPath();
		return bPassed;
	}
}

void FRutaDriveCheck::CheckGeometry(ARutaController& PC)
{
	auto* State = PC.GetWorld()->GetSubsystem<URutaGeometry>();
	auto* Camera = Cast<ARutaGeometryCamera>(PC.PlayerCameraManager);

	if (!Passage.IsValid() || !Camera)
	{
		Finish(false, TEXT("Falta el túnel o la cámara de geometría"));
		return;
	}

	const auto& West = *Passage->ElPinar;
	const auto& East = *Passage->LaPosta;
	const auto& Side = *Passage->Autopista;
	// En cada paso se deja terminar la interpolación antes de leer o capturar la imagen.
	Next = Elapsed + 1.1;

	switch (GeometryStep++)
	{
	case 0:
	{
		PC.SwitchView();

		if (State->Current() != ERutaGeometry::Euclidean || Camera->UsesAlternative(ERutaGeometry::Hyperbolic) ||
		    State->InPassage() || State->SetGeometry(State->Current()))
		{
			Finish(false, TEXT("Estado inicial de geometría inesperado"));
			return;
		}

		// Simular una recuperación entre el ingreso y el egreso.
		State->ForgetPath();
		State->Observe(West.GetComponentLocation() + West.GetForwardVector() * 200);
		State->Observe(West.GetComponentLocation() - West.GetForwardVector() * 200);

		if (!State->InPassage())
		{
			Finish(false, TEXT("No se registró la entrada a la galería"));
			return;
		}

		State->ForgetPath();
		State->Observe(East.GetComponentLocation() - East.GetForwardVector() * 150);
		State->Observe(East.GetComponentLocation() + East.GetForwardVector() * 150);

		if (State->Current() != ERutaGeometry::Euclidean || !Cross(*State, West, West) || !Cross(*State, West, Side))
		{
			Finish(false, TEXT("Falló la vuelta en U o el cruce hacia el ramal"));
			return;
		}

		break;
	}

	case 1:

		if (State->Current() != ERutaGeometry::Hyperbolic || Camera->Amount() != 0 || Camera->Weights().Hyperbolic != 1)
		{
			Finish(false, TEXT("El ramal no activó la proyección hiperbólica"));
			return;
		}

		Photo(TEXT("RutaHiperbolica3D"));
		Next = Elapsed + .22;
		break;
	case 2:
		PC.SwitchView();
		break;
	case 3:

		if (State->Current() != ERutaGeometry::Hyperbolic || Camera->Amount() >= 0 || Camera->Weights().Hyperbolic != 0)
		{
			Finish(false, TEXT("No se recuperó la lente hiperbólica original"));
			return;
		}

		Photo(TEXT("RutaHiperbolica"));
		Next = Elapsed + .22;
		break;
	case 4:
		PC.SwitchView();
		break;
	case 5:

		if (Camera->Weights().Hyperbolic != 1 || Camera->Amount() != 0 || !Cross(*State, Side, East))
		{
			Finish(false, TEXT("Falló el cambio directo entre ramas"));
			return;
		}

		break;
	case 6:

		if (State->Current() != ERutaGeometry::Spherical || Camera->Weights().Spherical != 1 || !Camera->IsClosed() ||
		    Camera->Amount() != 0)
		{
			Finish(false, TEXT("No se cerró el terreno de la esfera"));
			return;
		}

		Photo(TEXT("RutaEsferica3D"));
		Next = Elapsed + .25;
		break;
	case 7:
		PC.Pitch = 89.f;
		PC.SetControlRotation(FRotator(13, 0, 0));
		break;
	case 8:
		Photo(TEXT("RutaCenit"));
		Next = Elapsed + .25;
		break;
	case 9:
		PC.Pitch = -15.f;
		PC.SetControlRotation(FRotator(-15, 0, 0));
		PC.SwitchView();
		break;
	case 10:

		if (State->Current() != ERutaGeometry::Spherical || Camera->Amount() <= 0 || Camera->IsClosed() ||
		    Camera->Weights().Spherical != 0)
		{
			Finish(false, TEXT("No se activó la vista esférica"));
			return;
		}

		Photo(TEXT("RutaEsferica"));
		Next = Elapsed + .22;
		break;
	case 11:
	{
		PC.TogglePause();
		PC.ChooseHyperbolic();
		PC.ChooseSpherical();

		if (!Camera->UsesAlternative(ERutaGeometry::Hyperbolic) || Camera->UsesAlternative(ERutaGeometry::Spherical))
		{
			Finish(false, TEXT("Las preferencias del menú no son independientes"));
			return;
		}

		PC.ChooseHyperbolic();
		Photo(TEXT("RutaVistas"));
		// La pausa detiene el reloj del mundo. Continuar desde el reloj del motor.
		const auto Resume = FTickerDelegate::CreateWeakLambda(&PC,
		                                                      [&PC](float)
		                                                      {
			                                                      PC.TogglePause();
			                                                      return false;
		                                                      });
		FTSTicker::GetCoreTicker().AddTicker(Resume, .35f);
		break;
	}

	case 12:

		if (!Camera->IsClosed() || !Cross(*State, East, West))
		{
			Finish(false, TEXT("Falló la vuelta a El Pinar"));
			return;
		}

		break;
	default:

		if (State->Current() != ERutaGeometry::Euclidean || Camera->Amount() != 0 ||
		    Camera->Weights().Hyperbolic != 0 || Camera->IsClosed() || Camera->View().Frame.W != 0 ||
		    !Camera->View().Shift.IsZero() || State->InPassage())
		{
			Finish(false, TEXT("No se recuperó la vista euclídea"));
			return;
		}

		UE_LOG(LogTemp, Display,
		       TEXT("RUTA_PORTALES PASS vistas 3D, pausa y lentes originales, cambio directo y regreso"));
		Stage = FParse::Param(FCommandLine::Get(), TEXT("RutaTrafico")) ? EStage::Crossing : EStage::Loading;
		CrossingStart = Elapsed;
		Next = Elapsed;
		break;
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRutaGeometryTest, "Fletes.Ruta.Geometry",
                                 EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter)

/** @brief Comprueba límites del plano, continuidad de pantalla y alineación de indicadores.
 * @param Parameters Argumentos opcionales del ejecutor de Unreal.
 * @return Verdadero al terminar las comprobaciones.
 */
bool FRutaGeometryTest::RunTest(const FString& Parameters)
{
	const FVector Size(10, 300, 200);
	const FVector Start(-750, 0, 0), End(750, 0, 0);
	TestEqual(TEXT("Cruce rápido"), URutaPortal::Intersect(Start, End, Size).Get(-1.), .5);
	TestFalse(TEXT("Pasar cerca"), URutaPortal::Intersect(Start, Start * .5, Size).IsSet());
	TestFalse(TEXT("Por encima de la losa"), URutaPortal::Intersect({-5, 0, 201}, {5, 0, 201}, Size).IsSet());
	TestFalse(TEXT("Por afuera del arco"), URutaPortal::Intersect({-5, 301, 0}, {5, 301, 0}, Size).IsSet());
	TestTrue(TEXT("El borde pertenece a la boca"), URutaPortal::Intersect({-5, 300, 0}, {5, 300, 0}, Size).IsSet());
	TestTrue(TEXT("Parar en la salida"), URutaPortal::Intersect(Start, FVector::ZeroVector, Size).IsSet());
	TestFalse(TEXT("Continuar sin repetir"), URutaPortal::Intersect(FVector::ZeroVector, End, Size).IsSet());

	// En el eje de la ruta una distancia R se ve en la bola a 2 R tanh(1/2).
	const FVector Eye(0, 0, 300);
	const FVector ForwardPoint(10000, 0, 300);
	const FRutaProjection Ball = FRutaProjection::FromEye(Eye, Eye, 10000, 5000, 1, 0);
	TestTrue(TEXT("Distancia geodésica hiperbólica"),
	         Ball.Project(ForwardPoint).Equals(Eye + FVector(9242.34315, 0, 0), .001));
	TestTrue(TEXT("Ojo fijo"), Ball.Project(Eye).Equals(Eye, .0001));

	for (double X : {1000., 10000., 30000.})
	{
		const FVector P = Eye + FVector(X, 0, 0);
		const FVector Direction = (Ball.Project(P) - Eye).GetSafeNormal();
		const double Vertical = FVector::Dist(Direction, (Ball.Project(P + FVector::UpVector) - Eye).GetSafeNormal());
		const double Horizontal =
		    FVector::Dist(Direction, (Ball.Project(P + FVector::RightVector) - Eye).GetSafeNormal());
		TestTrue(TEXT("Misma escala angular en alto y ancho"), FMath::IsNearlyEqual(Vertical, Horizontal, 1.e-9));
	}

	const FRutaProjection Road = FRutaProjection::FromEye(Eye, FVector::ZeroVector, 10000, 5000, 1, 0);
	TestTrue(TEXT("El horizonte sigue debajo del ojo"), Road.Project(FVector(30000, 0, 0)).Z < Eye.Z);
	const FRutaProjection Sphere = FRutaProjection::FromEye(Eye, FVector::ZeroVector, 9700, 5000, 0, 1);
	const FVector Near = Sphere.Project(FVector(100, 0, 0)) - Eye;
	const FVector Far = Sphere.Project(FVector(60000, 0, 0)) - Eye;
	TestTrue(TEXT("El suelo rodea al observador"), Near.Z < 0 && Far.Z > Far.X);
	// Desde El Pinar un cartel de un metro a 200 m abarca cerca del doble de ángulo
	// en S³ que en la vista plana. Medir la abertura entre sus extremos, en radianes.
	const FVector StartEye(-400, 0, 300);
	const FRutaProjection Valley = FRutaProjection::FromEye(StartEye, FVector(15000, 0, 0), 6700, 5200, 0, 1);
	const FVector Left = Valley.Project(FVector(19600, -50, 0)) - StartEye;
	const FVector Right = Valley.Project(FVector(19600, 50, 0)) - StartEye;
	const double Width = FMath::Acos(FVector::DotProduct(Left.GetSafeNormal(), Right.GetSafeNormal()));
	const double FlatWidth = 2. * FMath::Atan(50. / FVector(20000, 0, 300).Size());
	TestTrue(TEXT("Ampliación angular en la esfera"), Width > 2. * FlatWidth && Width < 2.4 * FlatWidth);
	TestTrue(TEXT("Identidad euclídea"), FRutaProjection{}.Project(ForwardPoint) == ForwardPoint);

	for (double K : {-.35, -.16, 0., .16, .35})
	{

		for (int32 I = -10; I <= 10; ++I)
		{

			for (int32 J = -10; J <= 10; ++J)
			{
				const FVector2D Point(I * .1, J * .1);
				const FVector2D Source = FRutaLens::Sample(Point, K);

				if (FMath::Abs(Source.X) > 1 || FMath::Abs(Source.Y) > 1 ||
				    !FRutaLens::Display(Source, K).Equals(Point, .00015))
				{
					AddError(FString::Printf(TEXT("Indicador mal alineado en %s a %.2f"), *Point.ToString(), K));
					return false;
				}

			}

		}

	}

	return true;
}
#endif
